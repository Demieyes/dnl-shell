// Pictures loaded and decoded ahead of the moment they are shown, so they never blink in.
const decoded = new Map<string, Promise<void>>();
/** held on to, or the browser throws the decoded picture away and decodes it again in the middle of the show */
const kept: HTMLImageElement[] = [];

/** Resolves once the picture is decoded (or failed to load); the same promise for the same picture. */
export const ready = (url: string | undefined): Promise<void> => {
	if (!url) return Promise.resolve();
	if (!decoded.has(url)) {
		const img = new Image();
		img.src = url;
		if (/card-|background/.test(url)) kept.push(img);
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

// A card's backdrop is the scene out of focus. Softening the full-size picture as the card opened held everything up for 150 ms on
// a desktop (28 Dec 2026), so a small one is softened once, behind the title screen.
const softened = new Map<string, string>();
export const softPicture = (url: string | undefined) => (url ? softened.get(url) : undefined);
export const soften = async (url: string | undefined, blur: number, brightness: number, saturate: number) => {
	if (!url || softened.has(url)) return;
	const img = new Image();
	img.src = url;
	await img.decode().catch(() => undefined);
	if (!img.naturalWidth) return;
	const pic = document.createElement('canvas');
	const small = 720 / Math.max(img.naturalWidth, img.naturalHeight);
	pic.width = Math.round(img.naturalWidth * small);
	pic.height = Math.round(img.naturalHeight * small);
	const c = pic.getContext('2d');
	if (!c || !('filter' in c)) return;
	c.filter = `blur(${blur}px) brightness(${brightness}) saturate(${saturate})`;
	c.drawImage(img, -8, -8, pic.width + 16, pic.height + 16);
	const blob = await new Promise<Blob | null>((done) => pic.toBlob(done, 'image/jpeg', 0.9));
	if (!blob) return;
	const soft = URL.createObjectURL(blob);
	await ready(soft);
	softened.set(url, soft);
};
