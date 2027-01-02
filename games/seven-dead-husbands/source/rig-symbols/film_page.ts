import { Application, Container } from 'pixi.js';
import { bindAtlas } from '../../runtime/core/bind.ts'; import { loadAtlas } from '../../runtime/pixi/load.ts'; import { fetchSkeleton } from '../../runtime/format/load.ts'; import { SkeletonView } from '../../runtime/pixi/SkeletonView.ts';
let app: Application; const views: SkeletonView[] = [];
(window as any).W = {
	async start(ids: string[], cols: number, cell: number) { app = new Application(); await app.init({ width: cols * cell, height: Math.ceil(ids.length / cols) * cell, preference: 'webgl', background: 0x0c1f18, antialias: true, preserveDrawingBuffer: true, autoStart: false });
		for (const [i, id] of ids.entries()) { const data = await fetchSkeleton(`/own/${id}/${id.toLowerCase()}.l2db`); bindAtlas(data, await loadAtlas(`/own/${id}/${id.toLowerCase()}.atlas`) as any); const v = new SkeletonView(data, { autoUpdate: false }); const s = new Container(); s.addChild(v); v.scale.set(cell / 470); s.position.set((i % cols + .5) * cell, (Math.floor(i / cols) + .5) * cell); app.stage.addChild(s); views.push(v); } },
	play(n: string) { for (const v of views) v.state.setAnimation(0, n, false); },
	frames(n: number, dt: number) { const o: string[] = []; for (let i = 0; i < n; i++) { for (const v of views) v.update(dt); app.render(); o.push((app.canvas as HTMLCanvasElement).toDataURL('image/jpeg', 0.92).split(',')[1]); } return o; },
};
