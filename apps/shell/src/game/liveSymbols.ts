// Living symbols: each symbol's hand-drawn win clip, cut from its sheet of frames once and kept.
import { Assets, Rectangle, Texture, type Renderer } from "pixi.js";

import { game } from "./gameConfig";
import { fileUrl } from "./assets";
import { afterTitle } from "../shell/preload";

const live = game.liveSymbols;
const loaded = new Map<string, Texture[]>();

/** The frames of a symbol's win clip, or undefined while it loads or when the symbol has none. */
export const liveFrames = (id: string) => loaded.get(id);

/** How long a symbol's win clip runs at normal speed, in milliseconds. */
export const liveMs = (id: string) => live?.clips[id]?.ms ?? 0;

/** The clip frame's size against the symbol's cell; a clip filmed with more room round it has its own. */
export const liveScale = (id = "") => live?.clips[id]?.scale ?? live?.scale ?? 1;

/** Where the symbol's middle sits in the clip's frame, top to bottom (0.5: the middle). */
export const liveAnchor = (id: string) => ({ x: 0.5, y: live?.clips[id]?.anchorY ?? 0.5 });

/** Loads every clip behind the title screen, one after another, so the first win already plays its clip. */
/** With a renderer, each sheet also goes to the graphics card as it arrives, one a picture: nine of them went up together at the first
 *  press of Spin and held the game for 0.2 s (Dice Yard, 1 Jan 2027; rule 23: nothing is drawn for the first time in the middle of a spin). */
export const preloadLiveSymbols = async (renderer?: () => Renderer | undefined) => {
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
      const size = clip.frame ?? live.frame;
      const frames = Array.from({ length: clip.frames }, (_, index) => {
        const x = (index % live.cols) * size;
        const y = Math.floor(index / live.cols) * size;
        return new Texture({
          source: sheet.source,
          frame: new Rectangle(x, y, size, size),
        });
      });
      loaded.set(id, frames);
      const card = renderer?.() as unknown as { texture?: { initSource?: (source: unknown) => void } } | undefined;
      if (card?.texture?.initSource) {
        await new Promise((next) => requestAnimationFrame(next));
        card.texture.initSource(sheet.source);
      }
    } catch {
      // a clip that fails to load leaves the symbol with its usual win
    }
  }
};
