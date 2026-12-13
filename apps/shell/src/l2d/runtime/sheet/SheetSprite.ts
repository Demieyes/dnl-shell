// A frame atlas or cut-out sheet playing in PixiJS 8. MIT, our own code.
//
// The container's origin is the skeleton's origin, its units sheet pixels (scale it by 1 / sheet.scale
// for skeleton units). Pixel sheets draw with nearest textures on whole pixels.

import { Container, Sprite, Ticker } from 'pixi.js';
import type { LoadedSheet } from './load';
import { SheetPlayback, type PlayOptions } from './playback';

export interface SheetSpriteOptions {
	/** Advance with Pixi's shared ticker (default true); false to call update() yourself. */
	autoUpdate?: boolean;
	ticker?: Ticker;
}

export class SheetSprite extends Container {
	readonly playback: SheetPlayback;
	/** Skip updates while not visible. */
	pauseWhenHidden = true;
	private readonly sprites: Sprite[] = [];
	private ticker: Ticker | null = null;
	private shown = '';

	constructor(
		readonly sheet: LoadedSheet,
		options: SheetSpriteOptions = {},
	) {
		super({ label: 'llm2d-sheet' });
		this.playback = new SheetPlayback(sheet.clips, sheet.fps);
		if (options.autoUpdate ?? true) {
			this.ticker = options.ticker ?? Ticker.shared;
			this.ticker.add(this.onTick, this);
		}
	}

	private onTick(t: Ticker): void {
		if (this.pauseWhenHidden && !this.visible) return;
		this.update(t.deltaMS / 1000);
	}

	play(clip: string, opts?: PlayOptions): void {
		this.playback.play(clip, opts);
		this.refresh();
	}

	handOff(clip: string, opts?: PlayOptions): void {
		this.playback.handOff(clip, opts);
		this.refresh();
	}

	/** Advance time and show the frame it lands on. */
	update(delta: number): void {
		this.playback.update(delta);
		this.refresh();
	}

	private sprite(i: number): Sprite {
		let s = this.sprites[i];
		if (!s) {
			s = this.sprites[i] = new Sprite();
			s.roundPixels = this.sheet.profile === 'pixel';
			this.addChild(s);
		}
		s.visible = true;
		return s;
	}

	/** Show the playback's current frame (cheap when it has not changed). */
	refresh(): void {
		const clip = this.playback.clip;
		if (!clip) {
			for (const s of this.sprites) s.visible = false;
			this.shown = '';
			return;
		}
		const f = this.playback.frame;
		const key = `${clip}#${f}`;
		if (key === this.shown) return;
		this.shown = key;
		const { anchor } = this.sheet;
		let used = 0;
		if (this.sheet.frames) {
			const s = this.sprite(used++);
			s.texture = this.sheet.frames[clip][f];
			s.position.set(-anchor.x, -anchor.y);
		} else {
			const placements = this.sheet.layouts![clip][f];
			const parts = this.sheet.parts!;
			for (let k = 0; k < placements.length; k += 3) {
				const s = this.sprite(used++);
				s.texture = parts[placements[k]];
				s.position.set(placements[k + 1] - anchor.x, placements[k + 2] - anchor.y);
			}
		}
		for (let i = used; i < this.sprites.length; i++) this.sprites[i].visible = false;
	}

	override destroy(options?: Parameters<Container['destroy']>[0]): void {
		if (this.destroyed) return;
		this.ticker?.remove(this.onTick, this);
		this.ticker = null;
		super.destroy(options);
	}
}
