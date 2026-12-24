// Living symbols: each symbol's hand-drawn win clip, cut from its sheet of frames once and kept.
import { Assets, Rectangle, Texture } from "pixi.js";

import { game } from "./gameConfig";
import { fileUrl } from "./assets";
import { afterTitle } from "../shell/preload";

const live = game.liveSymbols;
const loaded = new Map<string, Texture[]>();

/** The frames of a symbol's win clip, or undefined while it loads or when the symbol has none. */
export const liveFrames = (id: string) => loaded.get(id);

/** How long a symbol's win clip runs at normal speed, in milliseconds. */
export const liveMs = (id: string) => live?.clips[id]?.ms ?? 0;

/** The clip frame's size against the symbol's cell. */
export const liveScale = () => live?.scale ?? 1;

/** Loads every clip behind the title screen, one after another, so the first win already plays its clip. */
export const preloadLiveSymbols = async () => {
  if (!live) return;
  await afterTitle;
  for (const [id, clip] of Object.entries(live.clips)) {
    const url = fileUrl(`symbols/live/${id}.webp`);
    if (!url) continue;
    try {
      const sheet: Texture = await Assets.load({
        src: url,
        data: { alphaMode: "premultiply-alpha-on-upload" },
      });
      const frames = Array.from({ length: clip.frames }, (_, index) => {
        const x = (index % live.cols) * live.frame;
        const y = Math.floor(index / live.cols) * live.frame;
        return new Texture({
          source: sheet.source,
          frame: new Rectangle(x, y, live.frame, live.frame),
        });
      });
      loaded.set(id, frames);
    } catch {
      // a clip that fails to load leaves the symbol with its usual win
    }
  }
};
