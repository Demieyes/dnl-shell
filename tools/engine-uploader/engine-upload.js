// DNL Studios - Engine uploader, run inside the signed-in Engine Studio page (a game's Files page).
// Gives the folder lent by engine-helper.ps1 (http://localhost:47321) to Engine's OWN front-end uploader, as if
// the folder had been picked with Import: Engine hashes, splits and uploads the files itself, skips files that have
// not changed, and removes files the new build no longer has (as its Import does). It never publishes:
// "Publish after upload" stays off. Set START to true to also press Engine's "Start upload".
(async () => {
	const START = globalThis.__dnlStart === true;
	// which folder: 'front' (a front end, index.html) or 'math' (a maths library, index.json); set globalThis.__dnlKind
	const KIND = globalThis.__dnlKind === 'math' ? 'math' : 'front';
	// globalThis.__dnlFolder: take this one folder by its exact name. Needed when helpers for other games are running too
	// (29 Dec 2026: a Daddy Issues helper was open while Hot Mess r6 and Wicker Husband r10 went up; without the name the
	// first helper found would have been uploaded into the wrong game).
	const wanted = globalThis.__dnlFolder ? new RegExp('^' + String(globalThis.__dnlFolder).replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '$') : KIND === 'math' ? /-math-[vr]\d+$/ : /-frontend-[vr]\d+$/;
	const m = location.pathname.match(/\/teams\/([^/]+)\/games\/([^/]+)\/files/);
	if (!m) return { error: 'Open a game\'s Files page in Engine first.' };
	const [, team, game] = m;

	// Engine's uploader module: the loaded chunk that defines the folder uploader (it has setDirectory and a
	// static get(team, game, directory)); its export letter is read from its export list
	let Uploader = null;
	const urls = [...new Set([...performance.getEntriesByType('resource').map((e) => e.name), ...[...document.querySelectorAll('link[rel=modulepreload],script[src]')].map((e) => e.href || e.src)].filter((u) => /\/_app\/immutable\/chunks\/[^/]+\.js$/.test(u)))];
	for (const u of urls) {
		const src = await fetch(u).then((r) => r.text());
		if (!src.includes('async setDirectory(') || !src.includes('publishAfterUpload')) continue;
		const mod = await import(u);
		Uploader = Object.values(mod).find((v) => typeof v === 'function' && typeof v.get === 'function' && v.prototype && 'setDirectory' in v.prototype);
		if (Uploader) break;
	}
	if (!Uploader) return { error: 'Could not find Engine\'s uploader in this page: Engine may have changed.' };

	// helpers answer on ports 47321-47325; the one lending the newest version (highest -vN) is used
	let info, list, BASE = null;
	for (let port = 47321; port <= 47325; port++) {
		const base = 'http://localhost:' + port;
		try {
			const i = await fetch(base + '/info').then((r) => r.json());
			if (!wanted.test(i.name)) continue;
			const v = +(i.name.match(/-v(\d+)$/)?.[1] ?? 0);
			if (!info || v > +(info.name.match(/-v(\d+)$/)?.[1] ?? 0)) { info = i; BASE = base; }
		} catch {}
	}
	if (!BASE) return { error: `No helper is lending a ${KIND === 'math' ? 'maths' : 'front-end'} folder: double-click the game's Start-Engine-helper bat on the PC.` };
	list = await fetch(BASE + '/list').then((r) => r.json());

	// the type a browser gives a file picked from disk, by extension (Engine stores it with the file)
	const TYPES = { html: 'text/html', htm: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', gif: 'image/gif', svg: 'image/svg+xml', ico: 'image/x-icon', avif: 'image/avif', mp3: 'audio/mpeg', ogg: 'audio/ogg', wav: 'audio/wav', m4a: 'audio/x-m4a', webm: 'video/webm', mp4: 'video/mp4', woff: 'font/woff', woff2: 'font/woff2', ttf: 'font/ttf', otf: 'font/otf', txt: 'text/plain', wasm: 'application/wasm', zip: 'application/zip', xml: 'text/xml' };
	const typeOf = (name) => TYPES[name.split('.').pop().toLowerCase()] ?? '';

	// a stand-in for the folder handle the browser's folder picker gives: names, kinds, values(), getFile(), resolve()
	class FileEntry {
		kind = 'file';
		constructor(name, path) { this.name = name; this.path = path; }
		async isSameEntry(o) { return o === this; }
		async getFile() {
			for (let tries = 0; ; tries++) {
				try {
					const r = await fetch(BASE + '/file/' + encodeURIComponent(this.path));
					if (!r.ok) throw new Error('status ' + r.status);
					const bytes = await r.arrayBuffer(); // (not blob(): it fails on big files in the pane, 31 Dec 2026)
					return new File([bytes], this.name, { type: typeOf(this.name), lastModified: Date.now() });
				} catch (e) {
					if (tries >= 3) throw e;
					await new Promise((ok) => setTimeout(ok, 500 * (tries + 1)));
				}
			}
		}
	}
	class DirEntry {
		kind = 'directory';
		children = new Map();
		constructor(name, path) { this.name = name; this.path = path; }
		async isSameEntry(o) { return o === this; }
		async *values() { yield* this.children.values(); }
		async *entries() { for (const [k, v] of this.children) yield [k, v]; }
		async *keys() { yield* this.children.keys(); }
		async resolve(entry) { return entry === this ? [] : entry.path.split('/').slice(this.path ? this.path.split('/').length : 0); }
	}
	const root = new DirEntry(info.name, '');
	for (const { path } of list) {
		const parts = path.split('/');
		let dir = root;
		for (let i = 0; i < parts.length - 1; i++) {
			const sub = parts.slice(0, i + 1).join('/');
			if (!dir.children.has(parts[i])) dir.children.set(parts[i], new DirEntry(parts[i], sub));
			dir = dir.children.get(parts[i]);
		}
		dir.children.set(parts.at(-1), new FileEntry(parts.at(-1), path));
	}

	const summary = () => ({ scanned: up.contents.size ?? up.contents.length,
		folder: info.name, files: info.count, mb: Math.round(info.bytes / 1048576),
		toUpload: up.pending.size, toMove: up.copying.size, unchanged: up.skipped.size, toRemove: up.deleted.size,
		uploaded: up.complete.size, failed: up.failed.size, publishAfterUpload: up.publishAfterUpload,
	});
	// Engine reads and fingerprints every file here (a few minutes for a big build): it runs on in the page, and
	// globalThis.__dnlStatus() reports how far it is
	const up = Uploader.get(team, game, KIND);
	globalThis.__dnlUp = up;
	const scanned = up.setDirectory(root);
	globalThis.__dnlStatus = () => ({ status: ['unselected', 'scanning', 'ready', 'uploading', 'complete', 'failed'][up.status], ...summary() });
	if (globalThis.__dnlNoWait) return { scanning: true, folder: info.name, files: info.count };
	await scanned;
	up.publishAfterUpload = false;
	if (!START) return { ready: true, ...summary() };
	globalThis.__dnlUpload = up.sync();
	return { started: true, ...summary() };
})();
