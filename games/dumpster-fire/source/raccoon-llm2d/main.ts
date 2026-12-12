// Side by side: the raccoon on LLM2D's FlipStage player (left) and as plain see-through video, switched the way the
// DNL shell switches it today (right). Both get the same "win" cue at the same moment.
import { Application, Container } from 'pixi.js';
import { PixiCharacter, type CharacterGraph } from './flipstage/character';
import { RACCOON_VIDEO, type RaccoonClipName } from './raccoonVideoClips';

const GRAPH: CharacterGraph<RaccoonClipName> = { rest: 'idle', accents: [], reactions: { win: { clip: 'win', lagMs: 300 }, tease: { clip: 'tease', lagMs: 300 }, letdown: { clip: 'letdown', lagMs: 500 }, bigwin: { clip: 'bigwin', over: ['win', 'tease'], lagMs: 300 } }, holds: {} };
const W = 1100, H = 700, S = 0.5; // design px per still px
const params = new URLSearchParams(location.search);
(async () => {
	const app = new Application();
	await app.init({ width: W, height: H, background: 0x243040, antialias: false, preference: 'webgl' });
	document.getElementById('stage')!.appendChild(app.canvas);
	const host = new Container();
	host.position.set(40, H - 768 - 10 + 60);
	app.stage.addChild(host);
	const status = document.getElementById('status')!;
	let ch: PixiCharacter<RaccoonClipName> | null = null;
	try {
		ch = await PixiCharacter.create(app.renderer, RACCOON_VIDEO, GRAPH, {
			url: (f) => 'assets/raccoon_video/' + f,
			screenPx: 540 * Math.min(devicePixelRatio, 2),
			blockStream: params.get('fs') === 'packs' ? undefined : 'blockstream.json',
			tier: params.get('tier') ?? undefined,
			phoneLight: false,
		} as any);
		host.addChild(ch.root);
		app.ticker.add((t) => ch!.tick(Math.min(t.deltaMS, 1000)));
		(ch as any).loadRest?.();
	} catch (e) {
		status.textContent = 'LLM2D player failed: ' + (e as Error).message;
	}
	// the plain video, placed so its still lines up with the left one, 520 px to the right
	const box = document.getElementById('video')!;
	const place = (v: HTMLVideoElement) => {
		v.style.position = 'absolute';
		v.style.left = 560 + 40 + (-173 / 0.7) * S + 'px';
		v.style.top = H - 768 - 10 + 60 + (-722 / 0.7) * S + 'px';
		v.style.width = (980 / 0.7) * S + 'px';
		v.style.height = (1772 / 0.7) * S + 'px';
	};
	const play = (name: string) => {
		// as the shell does: a new video element for each clip, started at once
		const v = document.createElement('video');
		v.src = `assets/${name}.webm`; v.muted = true; v.playsInline = true; v.autoplay = true; v.loop = name === 'idle';
		if (name !== 'idle') v.onended = () => play('idle');
		place(v);
		box.replaceChildren(v);
	};
	play('idle');
	const cue = (name = 'win') => { const ok = ch?.cue(name as any); play(name); return ok; };
	document.querySelectorAll<HTMLButtonElement>('button[data-cue]').forEach((b) => (b.onclick = () => cue(b.dataset.cue)));
	Object.assign(window as any, { __cue: cue, __stats: () => (ch ? { ...(ch as any).stats(), source: (ch as any).source } : null), __ready: true });
	setInterval(() => { if (ch) { const s: any = (ch as any).stats(); status.textContent = `LLM2D: ${(ch as any).source ?? ''} tier ${s.tier} ${s.format} | GPU ${(+s.gpuMB).toFixed?.(1) ?? s.gpuMB} MB | downloaded ${(+s.downloadedMB).toFixed?.(1) ?? s.downloadedMB} MB | late ${s.late ?? s.lateFrames ?? 0}`; } }, 500);
})();
