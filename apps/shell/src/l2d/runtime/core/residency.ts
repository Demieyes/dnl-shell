// Paged atlas pages (docs/FORMAT.md, `paged:`): pages a skeleton needs only around the moments it shows
// them, loaded ahead of those moments from the clips' own attachment keys and freed after, so the memory
// that counts is the peak resident, not the sum.
//
// Every image but the setup pose's can go on a paged page (`pagingGroups`: grouped by the clips that show
// it). A loader gives such a page `fetch` (load its texture) and `drop` (free it) and leaves it unready;
// the pager asks for it `lead` seconds before the playing clip shows any of its images, and before the clip
// ends for what the clips that may follow it open on (`Animation.next`, a host's chains; unknown: any clip,
// and what a queued clip opens on), and lets it go `linger` seconds after. Before any clip plays, what the
// entry clips (those no clip leads to) open on is held. Until a page is ready a slot keeps drawing what it
// drew last (the batcher's fallback): a late page never leaves a hole.

import type { AtlasPage } from './atlas';
import { AttachmentTimeline, type Animation } from './animation';
import { EmitterAttachment, MeshAttachment, RegionAttachment, type Attachment } from './attachments';
import type { SkeletonData } from './data';
import type { AnimationState, TrackEntry } from './state';

/** How far ahead a page is loaded and how long it is kept after its last use, seconds. */
export const PAGING = { lead: 0.5, linger: 0.25 };

/** A stretch of a clip, seconds (from inclusive, to exclusive). */
export interface Span {
	from: number;
	to: number;
}

function lookup(data: SkeletonData, slot: number, name: string): Attachment | null {
	const d = data.defaultSkin?.get(slot, name);
	if (d) return d;
	for (const s of data.skins) {
		const a = s.get(slot, name);
		if (a) return a;
	}
	return null;
}

/** When each attachment is on a slot in `anim` (the setup attachment until a slot's first key). */
export function attachmentSpans(data: SkeletonData, anim: Animation): Map<Attachment, Span[]> {
	const out = new Map<Attachment, Span[]>();
	const end = anim.duration;
	const put = (slot: number, name: string | null, from: number, to: number) => {
		if (!name || to <= from) return;
		const a = lookup(data, slot, name);
		if (!a) return;
		const list = out.get(a);
		if (list) list.push({ from, to });
		else out.set(a, [{ from, to }]);
	};
	const keyed = new Map<number, AttachmentTimeline>();
	for (const t of anim.timelines) if (t instanceof AttachmentTimeline) keyed.set(t.slot, t);
	data.slots.forEach((sd, i) => {
		const t = keyed.get(i);
		if (!t || !t.keyCount) {
			put(i, sd.attachment, 0, Math.max(end, 1e-6));
			return;
		}
		put(i, sd.attachment, 0, t.times[0]);
		for (let k = 0; k < t.keyCount; k++) put(i, t.names[k], t.times[k], k + 1 < t.keyCount ? t.times[k + 1] : Math.max(end, t.times[k] + 1e-6));
	});
	return out;
}

/** The image names an attachment draws from (a sequence's every frame). */
export function attachmentImages(a: Attachment): string[] {
	if (!(a instanceof RegionAttachment) && !(a instanceof MeshAttachment) && !(a instanceof EmitterAttachment)) return [];
	const path = (a as { path: string }).path;
	const seq = a.sequence;
	if (!seq) return [path];
	return Array.from({ length: seq.count }, (_, i) => seq.frameName(path, i));
}

/** The atlas pages an attachment draws from, once bound. */
export function attachmentPages(a: Attachment): AtlasPage[] {
	if (!(a instanceof RegionAttachment) && !(a instanceof MeshAttachment) && !(a instanceof EmitterAttachment)) return [];
	const seq = a.sequence;
	const regions = seq ? seq.regions : [a.region];
	return [...new Set(regions.filter((r) => !!r).map((r) => r!.page))];
}

/**
 * Which images go on paged pages, and their group; null for an image that stays resident: the setup pose
 * shows it (drawn before any clip plays). Images share a group, so a page, when the same clips first show
 * them within the same `lead`-long stretch: a page is loaded around its own moment, not a later image's.
 */
export function pagingGroups(data: SkeletonData, lead = PAGING.lead): Map<string, string | null> {
	const eager = new Set<string>();
	data.slots.forEach((sd, i) => {
		const a = sd.attachment ? lookup(data, i, sd.attachment) : null;
		if (a) for (const n of attachmentImages(a)) eager.add(n);
	});
	const when = new Map<string, Map<string, number>>();
	for (const anim of data.animations)
		for (const [a, spans] of attachmentSpans(data, anim))
			for (const n of attachmentImages(a)) {
				const m = when.get(n) ?? new Map<string, number>();
				m.set(anim.name, Math.min(m.get(anim.name) ?? Infinity, ...spans.map((x) => x.from)));
				when.set(n, m);
			}
	const sig = new Map<string, string>();
	for (const [n, m] of when)
		if (!eager.has(n))
			sig.set(n, [...m].map(([c, t]) => `${c}@${Math.floor(t / lead + 1e-6)}`).sort().join('\n'));
	const ids = new Map([...new Set(sig.values())].sort().map((s, i) => [s, `p${i + 1}`]));
	const out = new Map<string, string | null>();
	for (const n of when.keys()) out.set(n, sig.has(n) ? ids.get(sig.get(n)!)! : null);
	return out;
}

/** The clips that may follow `anim` (its `next`; unknown: every clip). */
export function successors(data: SkeletonData, anim: Animation): Animation[] {
	if (!anim.next) return data.animations;
	return anim.next.map((n) => data.findAnimation(n)).filter((a): a is Animation => !!a);
}

/** The clips a skeleton can open on: those no clip leads to (every clip unless every clip names its next). */
export function entryClips(data: SkeletonData): Animation[] {
	if (data.animations.some((a) => !a.next)) return data.animations;
	const led = new Set(data.animations.flatMap((a) => a.next!));
	const e = data.animations.filter((a) => !led.has(a.name));
	return e.length ? e : data.animations;
}

/** GPU memory of a page: RGBA8 with a full mip chain. */
export const pageBytes = (p: AtlasPage) => (p.width * p.height * 4 * 4) / 3;

/** When each paged page is needed in `anim`. */
export function pageSpans(data: SkeletonData, anim: Animation): Map<AtlasPage, Span[]> {
	const out = new Map<AtlasPage, Span[]>();
	for (const [a, spans] of attachmentSpans(data, anim))
		for (const p of attachmentPages(a)) {
			if (!p.paged) continue;
			const list = out.get(p) ?? [];
			list.push(...spans);
			out.set(p, list);
		}
	return out;
}

/** The pages with a span meeting [t0, t1] of a clip `d` long, the window wrapped round the loop when `wrap`. */
function within(spans: Map<AtlasPage, Span[]>, t0: number, t1: number, d: number, wrap: boolean, into: Set<AtlasPage>): void {
	const parts: [number, number][] = [[t0, t1]];
	if (wrap && d > 0) {
		if (t1 > d) parts.push([0, t1 - d]);
		if (t0 < 0) parts.push([t0 + d, d]);
	}
	for (const [p, list] of spans)
		if (!into.has(p) && list.some((s) => parts.some(([a, b]) => s.from <= b && s.to > a))) into.add(p);
}

export interface ResidentPeak {
	/** The always-resident pages but the plates' (bytes). */
	resident: number;
	/** The most the paged pages hold at once (bytes), and when (a clip and a time; no clip: before any plays). */
	paged: number;
	clip?: string;
	time?: number;
	/** Every paged page together (bytes): what they would cost resident. */
	pagedAll: number;
}

/**
 * The peak GPU memory of a skeleton whose atlas has paged pages, as the pager holds them: the resident pages
 * plus, at the worst moment, the paged pages held then: always what the entry clips open on (kept for the
 * next view); at each moment of each clip: what it shows within `lead` ahead and `linger` behind, near its end what the
 * clips that may follow it open on, and near its start what the clips that may lead to it ended on.
 */
export function residentPeak(data: SkeletonData, pages: AtlasPage[], o: Partial<typeof PAGING> = {}): ResidentPeak {
	const lead = o.lead ?? PAGING.lead;
	const linger = o.linger ?? PAGING.linger;
	const resident = pages.filter((p) => !p.plate && !p.paged).reduce((n, p) => n + pageBytes(p), 0);
	const pagedAll = pages.filter((p) => p.paged).reduce((n, p) => n + pageBytes(p), 0);
	let best: ResidentPeak = { resident, paged: 0, pagedAll };
	if (!pagedAll) return best;
	const spans = new Map(data.animations.map((a) => [a, pageSpans(data, a)]));
	const sum = (held: Set<AtlasPage>) => [...held].reduce((n, p) => n + pageBytes(p), 0);
	const start = new Set<AtlasPage>();
	for (const e of entryClips(data)) within(spans.get(e)!, 0, lead, e.duration, false, start);
	best = { resident, paged: sum(start), pagedAll };
	const leadsTo = new Map<Animation, Animation[]>(data.animations.map((a) => [a, []]));
	for (const a of data.animations) for (const n of successors(data, a)) leadsTo.get(n)?.push(a);
	for (const anim of data.animations) {
		const d = anim.duration;
		for (let f = 0; f <= Math.ceil(d * 30); f++) {
			const t = Math.min(f / 30, d);
			const held = new Set<AtlasPage>(start);
			within(spans.get(anim)!, t - linger, t + lead, d, false, held);
			if (t + lead > d) for (const n of successors(data, anim)) within(spans.get(n)!, 0, t + lead - d, n.duration, false, held);
			if (t < linger) for (const p of leadsTo.get(anim)!) within(spans.get(p)!, p.duration - (linger - t), p.duration, p.duration, false, held);
			const b = sum(held);
			if (b > best.paged) best = { resident, paged: b, clip: anim.name, time: t, pagedAll };
		}
	}
	return best;
}

// The pages' holders: a page is fetched when its first holder takes it and dropped when its last lets go.
const holders = new WeakMap<AtlasPage, number>();
const loading = new WeakMap<AtlasPage, Promise<void>>();

/** Take a paged page: fetched if no one holds it yet (it becomes ready when its texture arrives). */
export function acquirePage(p: AtlasPage): void {
	const n = (holders.get(p) ?? 0) + 1;
	holders.set(p, n);
	if (n > 1 || p.ready || loading.has(p) || !p.fetch) return;
	loading.set(
		p,
		p.fetch().then(
			(tex) => {
				loading.delete(p);
				if ((holders.get(p) ?? 0) > 0) {
					p.texture = tex;
					p.ready = true;
				} else p.drop?.(tex);
			},
			() => void loading.delete(p),
		),
	);
}

/** When a page held now is ready (or its fetch failed). */
export function pageLoaded(p: AtlasPage): Promise<void> {
	return loading.get(p) ?? Promise.resolve();
}

// Pages taken before any view plays (what the entry clips open on), handed to the first pager.
const prepared = new WeakMap<SkeletonData, AtlasPage[]>();

/**
 * Load what a paged skeleton's entry clips open on (its first `lead`), so the first clip never waits: call
 * once after binding (the export's loadSymbol does). The first view's pager takes the pages over.
 */
export async function preparePages(data: SkeletonData, lead = PAGING.lead): Promise<void> {
	if (prepared.has(data) || !PagePager.needed(data)) return;
	const want = new Set<AtlasPage>();
	for (const e of entryClips(data)) within(pageSpans(data, e), 0, lead, e.duration, false, want);
	const list = [...want];
	prepared.set(data, list);
	for (const p of list) acquirePage(p);
	await Promise.all(list.map(pageLoaded));
}

/** Let a paged page go: dropped (its texture freed) when no one holds it. */
export function releasePage(p: AtlasPage): void {
	const n = (holders.get(p) ?? 0) - 1;
	holders.set(p, Math.max(0, n));
	if (n > 0 || !p.ready) return;
	const tex = p.texture;
	p.ready = false;
	p.texture = null;
	p.drop?.(tex);
}

/** How many hold a page (for checks). */
export const pageHolders = (p: AtlasPage) => holders.get(p) ?? 0;

/**
 * Keeps one skeleton's paged pages loaded around the moments its clips show them: call `update` each
 * frame after the animation state advanced. Pages wanted: those the current clips show within `lead`
 * (wrapping a loop) and those the queued clips open on; each kept `linger` after it was last wanted.
 */
export class PagePager {
	private readonly spans = new Map<Animation, Map<AtlasPage, Span[]>>();
	private readonly held = new Map<AtlasPage, number>();
	private clock = 0;
	readonly lead: number;
	readonly linger: number;

	/** What the entry clips open on: held for as long as the pager lives, and handed on when it ends. */
	private readonly entry = new Set<AtlasPage>();

	constructor(
		private readonly data: SkeletonData,
		o: Partial<typeof PAGING> = {},
	) {
		this.lead = o.lead ?? PAGING.lead;
		this.linger = o.linger ?? PAGING.linger;
		for (const e of entryClips(data)) within(this.of(e), 0, this.lead, e.duration, false, this.entry);
	}

	/** True when the skeleton's atlas has paged pages (else a pager has nothing to do). */
	static needed(data: SkeletonData): boolean {
		for (const skin of data.skins) for (const [, , a] of skin.entries()) if (attachmentPages(a).some((p) => p.paged)) return true;
		return false;
	}

	private of(anim: Animation): Map<AtlasPage, Span[]> {
		let s = this.spans.get(anim);
		if (!s) this.spans.set(anim, (s = pageSpans(this.data, anim)));
		return s;
	}

	/** The pages the state wants now. */
	wanted(state: AnimationState): Set<AtlasPage> {
		// What the entry clips open on, always: a new view (the next round) never waits for it.
		const want = new Set<AtlasPage>(this.entry);
		for (const e of state.tracks) {
			if (!e) continue;
			const d = e.animation.duration;
			const t = e.animationTime;
			const ts = Math.max(e.timeScale, 1e-6);
			within(this.of(e.animation), t, t + this.lead * ts, d, e.loop, want);
			if (e.loop) continue;
			// Near the end: what comes next opens on: the queued clip, else every clip that may follow.
			const left = Math.max(0, d - e.trackTime) / ts;
			if (left >= this.lead) continue;
			if (e.next) {
				let at = left;
				for (let n: TrackEntry | null = e.next; n && at < this.lead; n = n.next) {
					within(this.of(n.animation), 0, (this.lead - at) * n.timeScale, n.animation.duration, n.loop, want);
					at += n.loop ? Infinity : n.animation.duration / Math.max(n.timeScale, 1e-6);
				}
			} else for (const n of successors(this.data, e.animation)) within(this.of(n), 0, this.lead - left, n.duration, false, want);
		}
		return want;
	}

	/** Take what is wanted, let go what has not been wanted for `linger`. `delta`: seconds since the last call. */
	update(state: AnimationState, delta: number): void {
		this.clock += Math.max(0, delta);
		for (const p of this.wanted(state)) {
			if (!this.held.has(p)) acquirePage(p);
			this.held.set(p, this.clock);
		}
		// The pages preparePages took: this pager holds what it wants of them now; let the rest go.
		const pre = prepared.get(this.data);
		if (pre?.length) {
			for (const p of pre) releasePage(p);
			prepared.set(this.data, []);
		}
		for (const [p, at] of this.held)
			if (this.clock - at > this.linger) {
				this.held.delete(p);
				releasePage(p);
			}
	}

	/** The pages this pager holds. */
	get pages(): AtlasPage[] {
		return [...this.held.keys()];
	}

	/**
	 * Let every page go but what the entry clips open on, kept for the skeleton's next view (as preparePages
	 * left it; a Crash played twice gets a new view the second time, at once).
	 */
	dispose(): void {
		for (const p of this.entry) acquirePage(p);
		prepared.set(this.data, [...(prepared.get(this.data) ?? []), ...this.entry]);
		for (const p of this.held.keys()) releasePage(p);
		this.held.clear();
	}
}
