// Pictures loaded and decoded ahead of the moment they are shown, so they never blink in.
const decoded = new Map<string, Promise<void>>();

/** Resolves once the picture is decoded (or failed to load); the same promise for the same picture. */
export const ready = (url: string | undefined): Promise<void> => {
	if (!url) return Promise.resolve();
	if (!decoded.has(url)) {
		const img = new Image();
		img.src = url;
		decoded.set(url, img.decode().catch(() => undefined));
	}
	return decoded.get(url)!;
};

// What the first spin does not need waits here until the title screen is up, then comes two files at a time.
const waiting: string[] = [];
let open = false;
let busy = 0;
const next = () => {
	while (open && busy < 2 && waiting.length) {
		busy += 1;
		ready(waiting.shift()).finally(() => {
			busy -= 1;
			next();
		});
	}
};
/** Pictures wanted soon, not now. */
export const later = (urls: (string | undefined)[]) => {
	for (const url of urls) if (url && !waiting.includes(url)) waiting.push(url);
	next();
};
let titleUp: () => void;
/** resolves once the title screen is up: what only a win needs waits for it (Cauldron Queen, Dec 2026: 5 MB of symbol clips came first) */
export const afterTitle = new Promise<void>((resolve) => (titleUp = resolve));
/** The title screen is up: let them come. */
export const openLater = () => {
	open = true;
	titleUp();
	next();
};

/** Safari and every iPhone browser draw a see-through clip in a solid box, so they get moving pictures instead (shell/Character.svelte). */
const ua = typeof navigator === 'undefined' ? '' : navigator.userAgent;
export const noAlphaVideo =
	/iPhone|iPad|iPod/.test(ua) ||
	(/Safari\//.test(ua) && !/Chrome|Chromium|CriOS|FxiOS|Edg|Android/.test(ua)) ||
	(typeof navigator !== 'undefined' && navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
