// Copied from LLM2D runtime/flipstage/store.ts (the Prepared type alone) at 9f66df9 by tools/flipstage/install.py. Do not edit here:
// change it in LLM2D and run the installer again.
export type Prepared =
	| { t: 'compressed'; data: Uint8Array; w: number; h: number; format: 'astc' | 'bc7'; ms: number; url?: string }
	| { t: 'rgba'; data: Uint8Array; w: number; h: number; ms: number; url?: string }
	| { t: 'bitmap'; bmp: ImageBitmap; ms: number };
