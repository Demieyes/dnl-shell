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
