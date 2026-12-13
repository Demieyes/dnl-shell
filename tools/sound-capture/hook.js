// DNL sound capture: study how a slot game uses sound.
// Open any plain file on the game's own site (one of its .js files, so the game is not running yet),
// set window.__dnlTarget to the game's full address, and run this. It loads the game into that
// page with hooks already in place, so every sound the game loads and plays is seen:
//   - each audio file it fetches (by URL) and the decoded sound it becomes
//   - every time a sound starts: when, which file, how fast, looping or not, and its volume path
//   - a recording of the whole mix
//   - markers you add (window.__dnlMark('spin')) so sounds can be matched to game events
// window.__dnlExport('name') downloads one name-capture.dnlcap file holding the mix (.webm), the log
// (.json) and the decoded sounds as 22 kHz mono 16-bit PCM (offsets in the log). unpack.py opens it.
// Study material only: nothing captured goes into our games.
(async () => {
	if (window.__dnlCapture) return 'already running';
	const target = window.__dnlTarget || location.href;
	const html = await (await fetch(target, { credentials: 'include' })).text();

	const t0 = performance.now();
	const now = () => Math.round(performance.now() - t0);
	const log = { page: location.origin + location.pathname, started: new Date().toISOString(), files: [], plays: [], marks: [], loads: [] };
	const urlOf = new WeakMap(); // ArrayBuffer -> url
	const idOf = new WeakMap(); // AudioBuffer -> file id
	const buffers = []; // [AudioBuffer, id]
	const AUDIO = /\.(mp3|ogg|wav|m4a|aac|webm|opus|flac)(\?|$)/i;

	// tag audio bytes with where they came from
	const origFetch = window.fetch;
	window.fetch = async function (input, init) {
		const response = await origFetch.call(this, input, init);
		const url = typeof input === 'string' ? input : input?.url;
		const origAB = response.arrayBuffer.bind(response);
		response.arrayBuffer = async () => {
			const ab = await origAB();
			if (url) urlOf.set(ab, new URL(url, location.href).href);
			return ab;
		};
		return response;
	};
	const xhrOpen = XMLHttpRequest.prototype.open;
	XMLHttpRequest.prototype.open = function (method, url, ...rest) {
		this.__dnlUrl = new URL(url, location.href).href;
		return xhrOpen.call(this, method, url, ...rest);
	};
	const respDesc = Object.getOwnPropertyDescriptor(XMLHttpRequest.prototype, 'response');
	Object.defineProperty(XMLHttpRequest.prototype, 'response', {
		get() {
			const value = respDesc.get.call(this);
			if (value instanceof ArrayBuffer && this.__dnlUrl) urlOf.set(value, this.__dnlUrl);
			return value;
		},
		configurable: true,
	});

	// name each decoded sound after its file
	const decode = BaseAudioContext.prototype.decodeAudioData;
	BaseAudioContext.prototype.decodeAudioData = function (ab, ok, fail) {
		const url = urlOf.get(ab) ?? `unknown-${log.files.length}`;
		const done = (buffer) => {
			const id = log.files.length;
			log.files.push({ id, url: url.split('?')[0], name: url.split('/').pop().split('?')[0], seconds: +buffer.duration.toFixed(3), channels: buffer.numberOfChannels, rate: buffer.sampleRate, at: now() });
			idOf.set(buffer, id);
			buffers.push([buffer, id]);
			return buffer;
		};
		const promise = decode.call(this, ab).then(done);
		if (ok || fail) promise.then(ok, fail);
		return promise;
	};

	// tap everything that reaches the speakers into a recorder
	const taps = new WeakMap();
	const tapFor = (ctx) => {
		if (!taps.has(ctx)) {
			const dest = ctx.createMediaStreamDestination();
			const recorder = new MediaRecorder(dest.stream, { mimeType: 'audio/webm;codecs=opus', audioBitsPerSecond: 160000 });
			const chunks = [];
			recorder.ondataavailable = (e) => e.data.size && chunks.push(e.data);
			recorder.start(1000);
			taps.set(ctx, { dest, recorder, chunks, startedAt: now() });
			(window.__dnlTaps ||= []).push(taps.get(ctx));
		}
		return taps.get(ctx);
	};
	const connect = AudioNode.prototype.connect;
	AudioNode.prototype.connect = function (target, ...rest) {
		const result = connect.call(this, target, ...rest);
		if (target instanceof AudioDestinationNode && this.context instanceof AudioContext) connect.call(this, tapFor(this.context).dest);
		return result;
	};

	// every sound start
	const start = AudioBufferSourceNode.prototype.start;
	AudioBufferSourceNode.prototype.start = function (when = 0, offset = 0, duration) {
		if (this.context instanceof AudioContext) {
			const id = this.buffer ? idOf.get(this.buffer) : undefined;
			const entry = { at: now(), file: id ?? null, name: id !== undefined ? log.files[id].name : null, rate: +this.playbackRate.value.toFixed(3), loop: this.loop, offset, duration: duration ?? null };
			log.plays.push(entry);
			// some engines set the pitch just after starting: read it again a moment later
			setTimeout(() => (entry.rate = +this.playbackRate.value.toFixed(3)), 30);
		}
		return start.call(this, when, offset, duration);
	};
	// sounds played through <audio> elements
	const mediaPlay = HTMLMediaElement.prototype.play;
	HTMLMediaElement.prototype.play = function () {
		if (this instanceof HTMLAudioElement) log.plays.push({ at: now(), file: null, name: (this.currentSrc || this.src).split('/').pop(), media: true, loop: this.loop, volume: this.volume });
		return mediaPlay.call(this);
	};

	window.__dnlMark = (label) => log.marks.push({ at: now(), label });
	window.__dnlStatus = () => ({ seconds: now() / 1000, files: log.files.length, plays: log.plays.length, marks: log.marks.length, recording: (window.__dnlTaps || []).map((t) => t.recorder.state) });

	const save = (blob, name) => {
		const a = document.createElement('a');
		a.href = URL.createObjectURL(blob);
		a.download = name;
		document.body.appendChild(a);
		a.click();
		a.remove();
	};
	// decoded sounds -> 22050 Hz mono 16-bit, packed end to end
	const pack = async () => {
		const parts = [];
		let offset = 0;
		for (const [buffer, id] of buffers) {
			const frames = Math.ceil(buffer.duration * 22050);
			if (!frames) continue;
			const off = new OfflineAudioContext(1, frames, 22050);
			const src = off.createBufferSource();
			src.buffer = buffer;
			src.connect(off.destination);
			src.start();
			const mono = (await off.startRendering()).getChannelData(0);
			const pcm = new Int16Array(mono.length);
			for (let i = 0; i < mono.length; i += 1) pcm[i] = Math.max(-32768, Math.min(32767, mono[i] * 32767));
			log.files[id].pcm = { offset, samples: pcm.length };
			offset += pcm.byteLength;
			parts.push(pcm);
		}
		return new Blob(parts, { type: 'application/octet-stream' });
	};
	// One download per game: browsers ask before a site saves a second file, so everything goes in one
	// .dnlcap file: 4 bytes (header length), a JSON header listing the parts, then the parts end to end.
	window.__dnlExport = async (tag = 'game') => {
		const tapsList = window.__dnlTaps || [];
		for (const tap of tapsList) if (tap.recorder.state === 'recording') tap.recorder.requestData();
		await new Promise((r) => setTimeout(r, 1500));
		const safe = tag.replace(/[^a-z0-9-]+/gi, '-').toLowerCase();
		log.exported = new Date().toISOString();
		log.recordings = tapsList.map((tap, i) => ({ file: `mix${i}.webm`, startedAt: tap.startedAt }));
		const parts = tapsList.map((tap, i) => ({ name: `mix${i}.webm`, blob: new Blob(tap.chunks, { type: 'audio/webm' }) }));
		parts.push({ name: 'sounds.pcm', blob: await pack() });
		parts.push({ name: 'log.json', blob: new Blob([JSON.stringify(log, null, 1)]) });
		const header = new TextEncoder().encode(JSON.stringify(parts.map((p) => ({ name: p.name, size: p.blob.size }))));
		const length = new Uint8Array(new Uint32Array([header.length]).buffer);
		save(new Blob([length, header, ...parts.map((p) => p.blob)]), `${safe}-capture.dnlcap`);
		return { recordings: tapsList.length, files: log.files.length, plays: log.plays.length };
	};
	window.__dnlCapture = log;

	// reload the game's document with the hooks above already in place
	history.replaceState(null, '', target);
	document.open();
	document.write(html);
	document.close();
	return 'capturing';
})();
