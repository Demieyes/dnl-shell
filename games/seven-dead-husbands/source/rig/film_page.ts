import { Application, Container } from 'pixi.js';
import { bindAtlas } from '../../runtime/core/bind.ts';
import { loadAtlas } from '../../runtime/pixi/load.ts';
import { fetchSkeleton } from '../../runtime/format/load.ts';
import { SkeletonView } from '../../runtime/pixi/SkeletonView.ts';
let app: Application, view: SkeletonView;
(window as any).W = {
	async start(file: string, atlas: string, w: number, h: number, scale: number, x: number, y: number) {
		app = new Application(); await app.init({ width: w, height: h, preference: 'webgl', backgroundAlpha: 0, antialias: true, preserveDrawingBuffer: true, autoStart: false });
		const data = await fetchSkeleton(file); bindAtlas(data, await loadAtlas(atlas) as any);
		view = new SkeletonView(data, { autoUpdate: false }); const s = new Container(); s.addChild(view); view.scale.set(scale); view.position.set(x, y); app.stage.addChild(s);
	},
	play(name: string, loop: boolean, mix: number) { view.state.setAnimation(0, name, loop, mix); },
	frames(n: number, dt: number) { const out: string[] = []; for (let i = 0; i < n; i++) { view.update(dt); app.render(); out.push((app.canvas as HTMLCanvasElement).toDataURL('image/png').split(',')[1]); } return out; },
};
